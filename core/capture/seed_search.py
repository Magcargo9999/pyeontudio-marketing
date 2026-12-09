"""몰아 찍기용 판 찾기: 여러 장면(캐릭터·마왕·난수·레벨)을 화면 없이 돌려 이긴 판/진 판을 기록한다.
사용: python3 core/capture/seed_search.py <게임> <결과.jsonl> <장면 이름 …> [--jobs 2] [--frames 4500]
  장면 이름 예: f_snail_eye_3_30 (adapter의 _fight 규칙)
결과 한 줄: {scene, win(프레임|-1), dead(프레임|-1), boss_min(%), exits(마왕방에서 나간 횟수), lv, route, syn, picks}
이미 결과 파일에 있는 장면은 건너뛴다(끊겨도 이어서 돌릴 수 있음).
"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from scene_sim import run

PER = """(i)=>{const G=__G,B=G.boss,P=G.P;const w=window;
 if(w.__ar===undefined){w.__ar=0;w.__ex=0;w.__bmin=101}
 if(G.arena&&!w.__ar)w.__ar=1; if(!G.arena&&w.__ar===1&&G.state==='play'){w.__ex++;w.__ar=2} if(G.arena&&w.__ar===2)w.__ar=1;
 if(B&&B.max)w.__bmin=Math.min(w.__bmin,Math.round(B.hp/B.max*100));
 if(G.state==='win'&&!w.__wf){w.__wf=i;w.__bmin=0} if(G.state==='dead'&&!w.__df)w.__df=i;
 if((w.__wf&&i>w.__wf+3)||(w.__df&&i>w.__df+3))w.__stop=1}"""
PROBE = """()=>{const G=__G,P=G.P,w=window;return {win:w.__wf||-1,dead:w.__df||-1,boss_min:w.__bmin,exits:w.__ex,lv:P.lvl,hp:Math.round(P.hp),max:P.max,route:P.route||'',
 syn:Object.keys(P.up||{}).filter(k=>(w.__SY||[]).some(y=>y.id===k)),picks:w.__cards.map(c=>c.lv+':'+c.names[c.pick])}}"""


async def worker(q, game, frames, out_path, lock):
    while True:
        try:
            s = q.get_nowait()
        except asyncio.QueueEmpty:
            return
        t0 = time.time()
        try:
            n, r = await run(game, s, frames, PROBE, PER)
            r['frames'] = n
        except Exception as e:  # 한 판이 죽어도 나머지는 계속
            r = {'error': str(e)[:300]}
        r['scene'] = s
        r['sec'] = round(time.time() - t0)
        async with lock:
            with open(out_path, 'a') as f:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(s, 'WIN' if r.get('win', -1) > 0 else ('dead' if r.get('dead', -1) > 0 else '-'), r.get('boss_min'), r.get('sec'), flush=True)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('game'); ap.add_argument('out'); ap.add_argument('scenes', nargs='+')
    ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--frames', type=int, default=4500)
    o = ap.parse_args()
    done = set()
    if os.path.exists(o.out):
        done = {json.loads(l)['scene'] for l in open(o.out) if l.strip()}
    q = asyncio.Queue()
    for s in o.scenes:
        if s not in done:
            q.put_nowait(s)
    lock = asyncio.Lock()
    await asyncio.gather(*[worker(q, o.game, o.frames, o.out, lock) for _ in range(o.jobs)])


asyncio.run(main())
